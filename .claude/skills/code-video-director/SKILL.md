---
name: code-video-director
description: Write the visual shot table for a code-rendered video (Reel or YouTube) in one of 3 formats and with the 5 director moves, formatted for Antigravity's render stack (hyperframes, gsap-skills, video-shotcraft, lemo-opuscar, ffmpeg). Use after the script is final and before render.
---

# Code Video Director

Claude writes the script and the shot table. Antigravity renders. Nothing for GSAP,
HyperFrames or Shotcraft is installed on Claude's side.

## Pick ONE format per video

| format | when | look |
|---|---|---|
| **A. Kinetic Dark UI Cards** | concepts, comparisons, numbers | dark background, cards that slide/scale in, big numerals, one accent colour |
| **B. Directed 8-Bit Cutaway + Speed HUD** | processes, "what happens inside", speed/time | pixel-art cutaway scene, a HUD showing a live value (V, A, Hz, ms) ramping |
| **C. Character + Floating Top HUD** | stories, mistakes, "you vs the circuit" | one simple character in scene, a HUD strip floating at the top with the key fact |

## The 5 director moves (every shot must respect all five)

1. **One light source.** State its direction once per scene; shadows and highlights agree with it.
2. **Camera moves ease out and land.** Every move ends in a hold; no constant drift, no linear moves.
3. **Breath before the reveal.** A 0.25-0.45 s pause right before each key reveal.
4. **Twos and smear frames.** Character/object motion animated on twos (12 fps feel on 24/30);
   fast moves get 1-2 smear frames.
5. **Sound hit on the exact frame.** Every reveal, impact or HUD change has an SFX cue on the
   frame it happens, not "around" it.

## Safe zone

- Vertical 1080x1920 (Reels, FB, Shorts-style cuts): all text and key action inside
  **x 90..950, y 240..1470**. Nothing important outside it.
- YouTube 16:9 1920x1080: keep text off the bottom 12% (player controls) and away from the
  edges; follow the composition's own margins.

## Shot table (the deliverable)

One row per shot. Times are seconds from video start and must line up with the per-scene
TTS durations (audio first).

| shot | t_in | t_out | VO line (verbatim) | format | visual | camera (ease, lands at) | breath (s) | reveal | text on screen (fits safe zone) | SFX @ frame | light |
|---|---|---|---|---|---|---|---|---|---|---|---|

Also emit the same rows as JSON (`shots.json`) with these keys:
`shot, t_in, t_out, vo, format, visual, camera, breath_s, reveal, on_screen_text, sfx:[{name, frame}], light`.

## Checks before hand-off

- One format only across the whole video.
- Every reveal row has `breath_s` between 0.25 and 0.45 and an SFX frame.
- On-screen text: max ~6 words per line, max 2 lines, and Antigravity's text-overflow frame
  check must pass on render.
- Script passed `curiosity-loop` with zero unjustified SKIP RISK flags.

Note: the exact input schema for hyperframes / gsap-skills / video-shotcraft is on
Antigravity's side and not visible from here. If a field name differs, Antigravity should map
the JSON keys above rather than Claude guessing.
