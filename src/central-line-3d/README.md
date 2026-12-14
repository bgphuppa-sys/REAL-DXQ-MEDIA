# Central line (right IJ) reel, 3D (Blender)

1. `tts.py`: generates the Kokoro voiceover from `vo_lines.json` (voice af_heart, speed 1.12). Word timings come from faster-whisper (`../pericardiocentesis/asr.py`).
2. `build_cvc.py`: builds the scene from BodyParts3D STLs (CC BY-SA 2.1 JP) using the `bpy` 5.x wheel. It writes `scene.blend` and `proj.json`.
3. `../pericardiocentesis-3d/render_all.py scene.blend frames/`: renders in Cycles on the CPU (552 frames at 720x1280, 24 fps). It resumes from where it stopped.
4. `audio.py`: synthesises the score, SFX and voiceover mix. `comp_cvc.py out.mp4`: adds the HUD, live ultrasound inset, quiz and captions at 1080x1920, 30 fps.
5. Mux the video and audio with ffmpeg, adjusting to -14 LUFS.

Shared timeline: `tl.py`.
