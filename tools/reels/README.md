# Reels from four third-party animation skills

Test bench for the four free Claude animation skills from the "Claude + 4 free tools" promo, adapted to this channel:
narration in the owner's cloned voice (`tools/narration/narrate.py`, PR 2), the Money Psychology palette
(navy `#1f2a44`, cream `#f6efe0`, gold `#e2a33a`, red `#c8452d`), captions and headlines inside the Reel safe zone
(x 90..950, y 240..1470), -14 LUFS. Everything renders in CI or a cloud sandbox, never on a personal machine.

| Skill | Upstream (pinned) | Example | Render |
|---|---|---|---|
| Papercraft | xikhar/papercraft @ 0419b9c (MIT) | `examples/papercraft-milk/` | three.js in headless Chromium, `capture.py` |
| Pixelcore | xikhar/pixelcore @ 8c77ab4 (MIT) | `examples/pixelcore-creep/` | WebGL2 pixel engine, `record.mjs` |
| C++ 3D Styles | petergpt/cpp-3d-styles @ 839fc73 (MIT) | `examples/cpp3d-compound/` | clang++ software rasteriser, no browser |
| Explainer video | doorlessai/explainer-video @ 47369c4 (MIT) | `adapt.py` + `examples/explainer-inflation/` | three.js + canvas, `render-video.mjs` |

## Steps
```sh
tools/reels/fetch_skills.sh                                   # clone the pinned commits into third_party/ (gitignored)
python tools/narration/narrate.py script.txt ref.wav out/      # own voice: narration.wav + narration.srt
# render the silent picture with the skill (see each .claude/skills/*-reel/SKILL.md), then:
python tools/reels/finish.py silent.mp4 out/narration.srt out/narration.wav reel.mp4 [--overlays overlays.json] [--keep-audio] [--nocaps]
```
`finish.py` burns the captions (cream chip, navy text, 30-character chunks), adds optional gold headlines, mixes the
voice over any paper or foley bed and loudness-normalises to -14 LUFS / -1.5 dBTP.

## Review notes (2026-12-19)
- Papercraft, Pixelcore: local-only code (servers bind 127.0.0.1); optional fal.ai image generation needs a key and consent.
- C++ 3D: no network calls, but every recipe compiles and runs C++ (`run.sh`): build and run inside `unshare -rn` or CI.
- Explainer video: default TTS `edge-tts` sends the script to Microsoft; `openspeaker-tts.mjs` sends it to a paid API
  via a referral link; `repo-ingest.mjs` calls the GitHub API; its SKILL.md tells the agent to advertise Renoise and
  OpenSpeaker links in deliveries. None of that is used here. Many styles are named after and modelled on real
  channels (Vox, Kurzgesagt, Economics Explained...): do not ship a channel look; re-skin to the brand (`adapt.py`).
