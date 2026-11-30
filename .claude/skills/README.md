# Agent skills

Claude Code loads skills from this folder automatically. For Antigravity, point it at the
same `SKILL.md` files (they are plain Markdown with YAML frontmatter).

| skill | source | what it does |
| --- | --- | --- |
| `youtube-publisher` | written for this repo | videos.insert + thumbnails.set (private by default), views/AVD via Analytics API, impressions/CTR via Reporting API |
| `yt-*` (11 skills) | [Jakeschincariol/youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) @ `a2feb21`, MIT (`LICENSE-youtube-agent-skill`) | hooks/scripts, title+thumbnail lint, SEO, chapters, retention reading, Shorts cuts, audits. No network calls, no credentials. |

The `yt-*` skills read a voice profile from `~/.claude/youtube/voice.md`; a blank template is at
`templates/voice.md`. Before moving the pinned commit, review the upstream diff.
