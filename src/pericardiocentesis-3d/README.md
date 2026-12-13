# Pericardiocentesis reel, 3D cut (Blender)

1. `build.py`: builds the scene from BodyParts3D STLs (CC BY-SA 2.1 JP). It needs the `bpy` 5.x wheel on Python 3.11 and writes `scene.blend` and `proj.json`.
2. `render_all.py scene.blend frames/`: renders 552 frames at 720x1280 / 24 fps in Cycles on the CPU. It can resume: frames already rendered are skipped.
3. `comp3d.py out.mp4`: adds bloom, upscales to 1080x1920 at 30 fps, and draws the game HUD, quiz and captions. It reuses the helpers in `../pericardiocentesis/render.py`.
4. Mux with the pixel cut's audio mix (same timeline, `../pericardiocentesis/tl.py`).
