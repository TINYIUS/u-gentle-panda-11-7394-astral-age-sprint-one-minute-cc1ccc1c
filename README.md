# Astral Age Sprint: One Minute of Star Magic

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/TINYIUS/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/TINYIUS/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

Entry for the make.fun bounty
[u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
(free entry; $2 winner takes all).

A 57-second vertical pilot for an 80s New Age space magic fantasy series,
made entirely from original material: original characters, original visuals,
original sound. No real people, no borrowed footage, art, music, logos or
characters from other properties.

## The video

A hooded traveller in a deep-violet cloak with silver trim, face hidden in
shadow, carries a chrome staff topped with a glowing crystal orb across a
world of magenta nebulae, chrome geometry and glowing sigils:

1. **Opening** — the traveller on a chrome ridge under a huge nebula sky, a
   golden sigil ring turning overhead.
2. **Crystal canyon** — walking between chrome crystals etched with glowing
   cyan runes.
3. **The sigil** — close-up: the staff raised, a golden sigil blooming,
   stars spiralling.
4. **The temple** — a floating chrome pyramid above a sea of nebula cloud.
5. **The portal** — a giant glowing star gate ringed with sigils.
6. **The crystal** — kneeling before a levitating crystal refracting
   rainbow light.
7. **The star map** — reading a glowing constellation chart on a chrome
   disc floating in space.
8. **Closing** — the traveller turns to the viewer, a small golden sigil
   shining in the open palm: the same traveller from the first shot,
   remembered by the last.

## How it was made

Direct video generation was unavailable on this machine (the media video
tool returns a lasting region restriction, HTTP 403), so the video was built
from 8 original still images generated for this entry with the image
generation tool, animated with ffmpeg:

- `stills-src/shot1.webp` … `shot8.webp` — the 8 original shots
  (1152×2048), generated from text prompts describing the same traveller,
  cloak, staff and world in an airbrushed 80s New Age style.
- `build_video.py` — the generator program. Each still plays as an 8-second
  shot with a slow zoom in or out (`zoompan`), the shots are joined with
  1-second crossfades (`xfade`) into a 57-second video, and the audio is an
  original synth-pad track synthesized from scratch in pure Python
  (layered sine chords Am9 → Fmaj7 → Cmaj7 → G6, sub bass, slow tremolo,
  feedback echo). No samples, no borrowed music.
- `video.mp4` — 1080×1920, H.264 + AAC, 57 s, ~30 MB.
- `keyframes.jpg` — the sheet of 8 stills, made from `video.mp4` with
  exactly the commands in the competition RULES (tile 4×2, 1004×886).

Rebuild the video with:

```
python3 build_video.py
```

Requires ffmpeg/ffprobe on PATH. `main.py` (stdlib only) copies
`keyframes.jpg` to `$MAKEFUN_OUTPUT_DIR/entry.png` and prints that path.
