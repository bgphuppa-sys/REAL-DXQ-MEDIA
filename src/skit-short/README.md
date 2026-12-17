# Short-format night-duty skits (#05 NBM samosa, #06 rakhi cuff)

These are about 19 s each. They have no freeze quiz and no end card; the pearl card plays over live action.

The pipeline is the same as `src/skit-numbers-lie/` (Kokoro TTS → faster-whisper word timings → Blender 5 Cycles plates at 540x960 @15 fps → PIL compositor at 1080x1920 @30 fps → synthesized chiptune/SFX → loudnorm to −14 LUFS).

- `build_short.py`: the set, cast (adds AUNTY with a saree and bun), props (samosa, tiffin, clipboard, pink paediatric cuff / adult cuff / rakhi), blocking and cameras. Select the skit with `SKIT_WORK` (its `src/tl.py` sets `SKIT`).
- `render_anim.py <scene.blend> <frames dir>`
- `comp_short.py`:
  - hook in frame 1 and a changing HUD
  - rings and callouts, one stamp
  - BP counter (cuff)
  - pearl card over action, tag prompt
  - progress bar
- `audio_short.py`: score + SFX + ducked VO
- `finish_short.sh <cover s>`: mux, two-pass loudnorm, cover, contact sheet
- `nbm/`, `cuff/`: `tl.py` timelines and `lines.json` scripts. `nbm/tex/` holds the new AUNTY faces and the crumb-moustache UNCLE.
