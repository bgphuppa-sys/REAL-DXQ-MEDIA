# Night-duty skit #02: "CODE STROKE" (voxel 3D sitcom + freeze-frame quiz, Blender)

This episode uses the same pipeline as `../skit-patient-nobody-wants/`. Set the working directory with `SKIT_WORK` (default `work/stroke`). The pixel font and HUD helpers come from `PERI_DIR`.

1. **Voices and timing.**
   - `faces.py tex`: pixel faces. New in this episode: `UNCLE_x` (right facial droop + drool) and `NEURO_{c,o,x}`.
   - `tts_multi.py assets vo lines.json`: Kokoro voices (NEURO = bm_lewis, narrator = af_heart).
   - `asr.py vo lines.json`: word timings.
   - The 15 fps RMS envelopes in `vo/env15.json` drive the lip sync.
2. **Scene.** `build_stroke.py` builds the corridor with the doors relabelled MEDICINE / NEURO / ICU.
   - A red CODE STROKE alarm strip and an area light pulse until the record scratch.
   - Props: the reflex hammer, the giant thrombolysis syringe, the dextrose syringe, and the intern's glucometer (in hand from frame 1, so the answer is hidden in plain sight).
   - 17 cut cameras.
3. **Render.** Run `render_all.py blend/scene.blend frames/`. Touch frames 195–284 first: the quiz freeze holds frame 194, so those frames are never rendered.
4. **Audio.** `audio_stroke.py <workdir> mix.wav`:
   - a code-stroke chase score, a quiz tick-tock and heartbeat, a dextrose rise, a victory theme, a sneaky theme and an outro
   - alarm, stamps, reflex taps, the charge-up, the freeze tape-stop, countdown beeps, glucometer beeps, the scratch, counter ticks and a level-up
5. **Composite.** `comp_stroke.py out.mp4` (`/dev/null t1,t2,...` for previews) draws:
   - the HUD (door-to-needle clock, CT scans, "GRBS ??" until the reveal) and the speaker-tag captions
   - stamps and the THROMBOLYSIS CHARGING bar
   - the A/B/C quiz with a 3-2-1 countdown
   - the GRBS 38 callout, the 38 → 112 counter, STROKE MIMIC DEFEATED and the REAL TALK end card
6. **Finish.** `finish.sh` runs the two-pass loudnorm to -14 LUFS (limited to -1.5 dBTP), muxes, exports the cover (quiz frame, 17.2 s) and builds a contact sheet.

The timeline is in `tl.py`: line starts, shots, KICK, RACE, Q0/Q1 (the quiz freeze), CD (3-2-1), SCRATCH, PUSH, GRBS1 and HIDE.
