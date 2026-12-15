# Tension pneumothorax → needle decompression reel, 3D (Blender), Boss #04

1. `tts.py`: generates the Kokoro voiceover from `vo_lines.json` (voice af_heart, speed 1.12). Word timings come from faster-whisper (`../pericardiocentesis/asr.py`).
2. `build_ptx.py` (execs `build_head.py`): builds the scene from BodyParts3D STLs (CC BY-SA 2.1 JP) with the `bpy` 5.x wheel.
   - Lungs: the right lung collapses towards the hilum, and an air pocket fills the space.
   - Mediastinum rig: shifts left; the neck veins swell.
   - Needle: the 4/5th ICS site is computed from rib 5 and rib 6 just anterior to the MAL; the needle has a speed-ramp pop.
   - Triangle of safety and chest drain to the apex.
   - 13 cut cameras bound to timeline markers.
   - Writes `scene.blend` and `proj.json` (2D projections for overlays).
3. `render_all.py scene.blend frames/` (resumable) or `render_chunk.py scene.blend frames/ <seconds>`: Cycles on the CPU, 557 frames at 720x1280, 24 fps.
4. `audio_ptx.py <workdir> mix.wav`: synthesised score + SFX (cut whooshes, pop, hiss, boss burst) + voiceover mix.
5. `comp_ptx.py out.mp4` (execs `comp_head.py`): bloom, grade, zoom punch on every cut, RGB-split glitches, HUD, quiz, air jet, captions. Output is 1080x1920 at 30 fps.
6. Mux with ffmpeg, adjusting to -14 LUFS.

Shared timeline: `tl.py` (cuts, physiology curves `collapse(t)` and `shift(t)`, beats).
