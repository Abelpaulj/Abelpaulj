# Agent skills

Claude Code loads skills from this folder automatically. For Antigravity, point it at the
same `SKILL.md` files (they are plain Markdown with YAML frontmatter).

| skill | source | what it does |
| --- | --- | --- |
| `youtube-publisher` | written for this repo | videos.insert + thumbnails.set (private by default), views/AVD via Analytics API, impressions/CTR via Reporting API |
| `curiosity-loop` | written for this repo | flags script lines that close a question without opening one ("skip risk") |
| `code-video-director` | written for this repo | shot tables: 3 formats, 5 director moves, vertical safe zone x 90..950 y 240..1470 |
| `fb-reels` | written for this repo | Facebook Page Reels: -14 LUFS, 1080x1920, caption rules |
| `lemo-opuscar-fetch` | wrapper around [lemomo-ai/lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) @ `439b98a` | fetches a pinned style into the render job; not vendored (docs are CC BY-NC) |
| `yt-monetize` | from [AgriciDaniel/claude-youtube](https://github.com/AgriciDaniel/claude-youtube) @ `84c3fa6`, MIT | monetisation plan only (the rest of that pack is not installed) |
| `ig-*` (13 skills) | [Jakeschincariol/instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) @ `d03c56b`, MIT (`LICENSE-instagram-agent-skill`) | reels, captions, carousels, humanizer, profile, audits. Stdlib only, no network calls in code. |
| `yt-*` (11 skills) | [Jakeschincariol/youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) @ `a2feb21`, MIT (`LICENSE-youtube-agent-skill`) | hooks/scripts, title+thumbnail lint, SEO, chapters, retention reading, Shorts cuts, audits. No network calls, no credentials. |

The `yt-*` skills read a voice profile from `~/.claude/youtube/voice.md`; a blank template is at
`templates/voice.md` (Instagram: `templates/voice-instagram.md`). Before moving the pinned commit, review the upstream diff.
