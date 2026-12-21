# "Every specialty's first move" series engine (Blender voxel skits)

This is the engine behind the follow-ups to the troponin reel. Each reel goes one line per specialty, every 1–2 s. Each specialty has a colour name tag. The cast runs into a twist, a 3-second answer card (the save trigger) and a "tag the one who…" CTA (the share trigger).

Episodes in `ep/`:
- `sodium`: Na 118. Psychiatry wins.
- `bp`: BP 220/130, urgency vs emergency.
- `fever`: post-op day 3 fever, the 5 W's. Atelectasis is debunked.
- `ankles`: amlodipine oedema. Everyone is wrong; the nurse reads the drug chart.

## How it works

1. **Faces.** Run `faces_spec.py tex <numbers-lie faces.py>`. It writes 16x16 pixel faces per role in four states: `c` closed, `o` open, `x` shocked, `s` smug.
2. **Textures.** Run `props_tex.py tex assets`. It makes the bedside monitor for each episode, the whiteboard, the drug chart, the window and the poster.
3. **Voices.** Run `tts_multi.py assets ep/<ep>/vo ep/<ep>/lines.json`. These are Kokoro voices, with a phoneme fix table for labetalol, atelectasis, myxoedema, meropenem and amlodipine. Then:
   - `asr.py` checks the words.
   - `env.py` builds the 15 fps mouth envelope.
4. **Stills.** Run `EP=<ep> SPP=16 blender-python build.py`. It builds the ward and the cast from `ep.json`, then renders only the stills the edit needs. These are close-ups as `<ROLE>_<pose>_<face>.png`, plus inserts: `mon`, `feet`, `chart`, `bag`. Lip-sync is done later by switching the `c`/`o` stills, so there is no frame-by-frame render. Each reel takes about 20 stills, around 8 minutes on CPU.
5. **Finish.** Run `finish.sh <ep> <cover-sec>`. It runs `audio.py` (original chiptune bed, whoosh per cut, ding and record scratch, VO ducking), then `comp.py`, then a two-pass loudnorm to -14 LUFS. `comp.py` handles:
   - punch-in per cut and a slow push
   - the yellow title bar, colour chips and 2-word captions with keywords in yellow
   - the answer card and the CTA

Edit an episode by changing `ep.json` `seq`. The entries are:
- line: `k`, `shot`, `pose`, optional `v` / `v2` / `insert` / `sfx`
- `react`
- `grid`
- `card`
- `cta`
