---
name: papercraft-reel
description: Make a Money Psychology Reel in pop-up paper style (xikhar/papercraft, pinned) narrated in the owner's cloned voice. Use for paper diorama, pop-up book or cut-paper explainers.
---
# Papercraft reel

Upstream: xikhar/papercraft @ 0419b9c (MIT), fetched by `tools/reels/fetch_skills.sh` into `third_party/papercraft`.
Read its `skills/papercraft/SKILL.md` for the look (laws 1-12, paper spec) and `references/motion.md` section 11 for film wiring.

## Channel rules (override upstream defaults)
- Render only in CI or a cloud sandbox. Never on the owner's Mac.
- three.js comes from `third_party/vendor/three.module.js` (pinned r187), never the jsdelivr CDN: point the page's import map there.
- No image generation (fal.ai) unless the owner asks for it in this conversation.
- Palette: navy `#1f2a44`, cream `#f6efe0`, gold `#e2a33a`, red `#c8452d`; derive the rest from the subject.
- Voice: write `script.txt` (one short sentence per line), run `tools/narration/narrate.py`, then time `H.cue()` rises and
  the camera glide to the SRT. The film length is the narration plus ~1.2 s.
- Captions and headlines come from `tools/reels/finish.py`, not from page HTML (HTML forces the slow PNG capture path).

## Steps
1. Copy `tools/reels/examples/papercraft-milk/` as a start: `index.html` (import map) + `scene.js` (your world).
2. Stills: `python -I third_party/papercraft/skills/papercraft/scripts/capture.py <assets-copy> --page <dir>/index.html a:time=3 b:time=12 --size reel`
3. Film: same with `film:timeline=<sec>,30 --size reel --audio --verify-frames 4` (about 1 frame/s on a 4-core CPU runner: ~10 min for 20 s).
4. `python tools/reels/finish.py frames/film.mp4 narration.srt narration.wav reel.mp4 --keep-audio --overlays overlays.json`
5. Check stills at 2, 6, 11, 17 s: subject in frame when the voice names it, captions inside y 240..1470.

## Known limits
- No characters with faces beyond simple paper dolls; text inside cards is small and soft through the tilt-shift lens.
- Software WebGL in CI: about 1 fps. Keep reels under 30 s or budget the runner time.
