---
name: youtube-publisher
description: Upload a rendered MP4 and thumbnail to YouTube (private by default) and pull per-video views, retention and impressions CTR for batch audits. Use for publish steps and AUDIT BATCH runs in GitHub Actions.
---

# YouTube publisher

Stdlib-only Python. Credentials come only from env vars (GitHub Secrets):
`YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`.
Never write tokens or `client_secret*.json` into the repo. Scripts refuse to contact any
host other than Google's OAuth and YouTube API hosts.

## Refresh token scopes

Mint the refresh token with all of these, or the matching script fails with HTTP 403:
- `https://www.googleapis.com/auth/youtube.upload` (videos.insert, thumbnails.set)
- `https://www.googleapis.com/auth/yt-analytics.readonly` (analytics.py, reach.py)

The OAuth consent screen must be "In production"; tokens from a "Testing" app expire after 7 days.

## Upload

```bash
python3 .claude/skills/youtube-publisher/scripts/upload.py out/video.mp4 out/meta.json --thumbnail out/thumb.png
python3 .claude/skills/youtube-publisher/scripts/upload.py out/video.mp4 out/meta.json --dry-run   # no network
```

`meta.json`: `title`, `description`, `tags`, `categoryId` (default 28), optional `privacyStatus`, `publishAt`.

- Uploads are **private** unless `ENABLE_PUBLIC_UPLOAD=true` is set. During the trial, leave it unset.
- Even with the flag on, Google locks every upload to private while the Google Cloud project
  is unaudited. Public uploads need the YouTube API Services compliance audit to pass.
- Custom thumbnails need a phone-verified channel; otherwise thumbnails.set returns 403.
- Every upload sets `containsSyntheticMedia: true` (AI voice/visuals disclosure). Don't remove it.
- Each upload costs about 1,600 of the default 10,000 daily quota units, so 6 uploads/day fit.

## Metrics for AUDIT BATCH

```bash
# views + averageViewPercentage (AVD %) per video
python3 .claude/skills/youtube-publisher/scripts/analytics.py --start 2026-11-01 --end 2026-11-29 --video ID1 ID2
# impressions + CTR: run setup ONCE, reports appear ~1-2 days later
python3 .claude/skills/youtube-publisher/scripts/reach.py setup
python3 .claude/skills/youtube-publisher/scripts/reach.py fetch --since 2026-11-01 --video ID1 ID2
```

The Analytics API does not return impressions or CTR, so CTR comes from the Reporting API
reach report (`channel_reach_basic_a1`). Check the first real fetch against YouTube Studio's
CTR for one video before trusting the batch thresholds (fail CTR < 3% or AVD < 35%;
breakout CTR >= 6% and AVD >= 50%, from `schedule/pipeline_config.json`).
