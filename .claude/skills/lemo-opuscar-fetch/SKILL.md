---
name: lemo-opuscar-fetch
description: Get a Lemo-Opuscar animation style (99 code-rendered styles - paper, voxel, pixel, clay, halftone...) into a CI render job at a pinned commit, and write scripts/shot tables that name the style. Use when a video or segment should use an Opuscar style.
---

# Lemo-Opuscar (pinned fetch)

Source: https://github.com/lemomo-ai/lemo-opuscar, pinned to `439b98a` (reviewed 2026-11-30).

## Why it is fetched, not copied into this repo

- About 257 MB.
- Licence split: code is MIT, but every Markdown doc (each `STYLE.md`, the guides) is
  **CC BY-NC 4.0**, plus a permission to follow and adapt them for your own films, commercial
  ones included. That permission does not cover republishing the docs, and this repo is public.
- **Films you make with it are yours, commercial use included, no credit required.**
- Excluded from any licence: the Clawd character, third-party logos/UI, six demo narration
  tracks. Never reuse those in our videos.

## Use

In the render job (GitHub Actions or Antigravity), never on the user's Mac:

```sh
sh .claude/skills/lemo-opuscar-fetch/scripts/fetch.sh "$RUNNER_TEMP/opuscar" circuit-board oscilloscope-math
```

Then read `$RUNNER_TEMP/opuscar/styles/<slug>/STYLE.md` and follow it. The list of slugs is in
`styles/README.md`. Ones that suit electronics explainers: `circuit-board`, `oscilloscope-math`,
`iso-infographic`, `assembly-line-diagram`, `flat-space-explainer`, `whiteboard`, `chalkboard`.

## Notes

- Its renderer is a headless-browser pipeline (`core/render/*.mjs`) -> ffmpeg. It is **not
  Remotion**. Either render a segment with it and splice the MP4 in, or port the STYLE.md
  techniques into a Remotion composition.
- Voice: use our Kokoro setup. Its `tts_zh.py` uses edge-tts (online, blocked in our cloud).
- The upstream `setup.sh` normally fetches the latest `main` and hard-resets on every run;
  `fetch.sh` pins the commit and sets `lemo.managed=false` so that does not happen.
- Optional credit in descriptions: "Style: Lemo-Opuscar by Lemomo (LemoLab)".
