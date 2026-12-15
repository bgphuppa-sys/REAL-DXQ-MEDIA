# Night-duty skit #01: "The patient nobody wants" (voxel 3D sitcom, Blender)

This reel is original. The characters, set and faces are built from Blender primitives plus 16x16 pixel-face textures, and no third-party models, audio or footage are used. The working directory is set with `SKIT_WORK` (default `work/skit`), and the pixel font and HUD helpers come from `PERI_DIR` (the pericardiocentesis reel workspace).

1. **Voiceover.** `tts_multi.py` generates the cast's lines from `lines.json` with Kokoro-onnx (one voice per department), and writes `vo/<key>.wav`. `asr.py` then takes word timings from faster-whisper and writes `vo/words.json`.
2. **Textures.** `faces.py` draws the pixel faces into `tex/` (`{MED,SURG,ORTHO,INTERN,UNCLE}_{c,o,x}.png`: closed, open and shocked) and `film.png`, the CT film.
3. **Scene.** `build_skit.py` builds the hospital corridor and keyframes the whole scene. It runs on the `bpy` 5.x wheel (`SKIT_FPS=15 SKIT_SPP=8`).
   - The set: three neon department doors, a CT gantry, a wall clock, a nursing desk and the uncle's bed rig.
   - The urine bag fills between `BAG0` and `BAG1`.
   - Five characters, each with a head, arm pivots and face materials. Lip sync comes from the VO RMS envelope.
   - 21 cut cameras are bound to timeline markers.
   - It writes `blend/scene.blend` and `proj.json`.
   - Blender 5 ignores the keyframe-interpolation preference for Python keys. The script therefore sets CONSTANT/LINEAR/BEZIER per key through `anim_utils` channelbags.
4. **Render.** Run `render_all.py blend/scene.blend frames/` (resumable) or `render_chunk.py`. This is Cycles on the CPU: 594 frames at 540x960, 15 fps.
5. **Audio.** `audio_skit.py <workdir> mix.wav` synthesizes everything in Python:
   - a sitcom-bounce chiptune, with a chase tempo for the montage and silence on the record scratch
   - stamp thuds, bed rolls, hammer TINKs, BONK, ping-pong, the scratch, the catheter hiss and counter, and the boss chime
   - the ducked VO mix
6. **Composite.** `comp_skit.py out.mp4` builds the final 1080x1920 30 fps picture: LANCZOS upscale, grade, zoom punches, speed lines, rubber stamps, pop text, the referral HUD, speaker-tag captions, the catheter counter and the REAL TALK end card. `comp_skit.py /dev/null t1,t2,...` writes preview PNGs instead.
7. **Mux.** Mux with ffmpeg and run two-pass loudnorm to -14 LUFS.

The shared timeline is in `tl.py`: line starts, shots and cuts, plus gag beats such as KICK, SWING, TAPS, SCRATCH, BAG and MONTAGE.
