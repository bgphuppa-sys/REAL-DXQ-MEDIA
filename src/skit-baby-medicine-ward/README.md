# Night-duty skit #02: "POV: a baby is coming. This is the medicine ward." (voxel 3D sitcom, Blender)

This is the sequel to skit #01 (`src/skit-patient-nobody-wants/`) and runs on the same pipeline. Everything is original: Blender primitives, 16x16 pixel-face textures, Kokoro-onnx voices, and music and SFX synthesized in Python. The scripts were run from a scratch workspace, so absolute work paths in `_head.py`, `_c_head.py`, `build_labour.py`, `comp_labour.py` and `finish.sh` need to be pointed at your own working directory.

1. **Voiceover.** `tts_multi.py` reads `lines.json` (11 lines: MUM, MED, SURG, OB on the phone, INTERN, NARR) and writes `vo/<key>.wav`. `asr.py` writes `vo/words.json` (word timings) and `vo/env15.json` (the RMS lip-sync envelope at 15 fps).
2. **Textures.** `faces.py` draws `tex/`. New in this reel: `MUM_{c,o,x}` (long hair, sweat, and a smile for the x frame), `BABY_{c,o,x}`, and `INTERN_x` redrawn as a shocked face.
3. **Scene.** `build_labour.py` is `_head.py` + `_char.py` + `_help.py` + `_body.py` + `_render.py` concatenated. It runs on the `bpy` 5.x wheel (15 fps, SPP 8).
   - The set: MEDICINE, SURGERY and LABOUR neon doors, a red OT IN USE sign, a clock at 3:00, and the patient's trolley with a tented drape, an IV pole and a baby bundle.
   - Props switch on and off with keyed visibility: two phones, a towel, blue gloves for the intern and the swaddled baby.
   - Every character gets a baseline EXPR key at frame 1. Without it, Blender extrapolates the first expression key backwards.
   - 19 cut cameras are bound to timeline markers. It writes `blend/scene.blend` and `proj.json`.
4. **Render.** `render_sel.py blend/scene.blend frames/` renders every frame except the two held stretches (the quiz pause and the end card), which the compositor fills with a held plate. It is resumable. `stills.py` renders quick previews.
5. **Audio.** `audio_labour.py <workdir> mix.wav`: a bounce chiptune by section, phone rings with the OB voice through a telephone band filter, bed roll, screech, record scratch, heartbeat, quiz ticks, countdown beeps, a synthesized baby cry, a fanfare and the end sting.
6. **Composite.** `comp_labour.py out.mp4` (or `comp_labour.py /dev/null t1,t2` for preview PNGs) at 1080x1920 30 fps: the hook text, the referral HUD with OBS ETA and BABY ETA, the phone card, stamps, the A/B/C quiz with a 3-2-1 countdown, the verdict box, the "SECRET BOSS DEFEATED" layer and the REAL TALK card.
7. **Finish.** `finish.sh` runs audio and composite, muxes with two-pass loudnorm to -14 LUFS, grabs the cover at 0.6 s and writes a QA contact sheet.

The shared timeline is in `tl.py`: line starts, shots, and beats such as KICK, RACE0/RACE1, SCRATCH, CROWN, Q0/Q1, BABY, POINT and HOLDE.
