---
name: pixelcore-reel
description: Make a Money Psychology Reel as lit, moving pixel art (xikhar/pixelcore, pinned) narrated in the owner's cloned voice. Use for retro, 16-bit or pixel-art explainers.
---
# Pixelcore reel

Upstream: xikhar/pixelcore @ 8c77ab4 (MIT) in `third_party/pixelcore`. Read `skills/pixelcore/SKILL.md` (six families, laws, frame spec).

## Channel rules
- CI or cloud sandbox only. Chrome comes from the runner (`CHROME_PATH`); `serve.mjs` binds 127.0.0.1.
- Art size 180x320, upscaled x6 to 1080x1920 (whole-number scale, law 1).
- Palette ramps built from the brand colours; signs and windows are real lights (law 8).
- Voice and captions as in `tools/reels/README.md`; the page takes `?T=<seconds>&on=<t1,t2,...>` for beats timed to the SRT.

## Steps
1. `node third_party/pixelcore/skills/pixelcore/scripts/new-project.mjs work --kind film --size 180x320`
2. Copy `tools/reels/examples/pixelcore-creep/brief.json` and `main.js` over the new project's files, edit the brief, then
   `node .../refkit.mjs plan --brief brief.json --out plan.json` (fix its PLAN: lines).
3. Look: `node .../shot.mjs index.html --out shots/first.png --view final,light --scale 2`
4. Record: `node .../record.mjs "index.html?T=21&on=6.4,7.75,8.96" --out clips/film.mp4 --seconds 21 --fps 30 --mode step --upscale 6`
5. `python tools/reels/finish.py clips/film.mp4 narration.srt narration.wav reel.mp4`

## Known limits
- Slowest of the four in CI: software WebGL2 records about 5-10 s per frame at 1080x1920 output. Record at 15 fps or the art size and upscale with ffmpeg if time matters.
- People need the figure kit (`references/characters.md`); the example uses none.
