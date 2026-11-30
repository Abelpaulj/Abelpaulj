# Channel pipeline rules

- **YouTube:** long-form only, **8-10 minutes**, 16:9 1920x1080. **No YouTube Shorts** for the
  first months (mid-roll ads need 8:00+ videos; goal about EUR 500/month).
- **Vertical (Instagram Reels, Facebook Reels):** 1080x1920, safe zone **x 90..950, y 240..1470**.
- **Split of work:** Claude writes scripts, shot tables, captions and metadata. Antigravity renders
  (hyperframes, gsap-skills, video-shotcraft, lemo-opuscar, ffmpeg) and runs text-overflow frame checks.
  Renders and uploads run in GitHub Actions, never on the user's Mac.
- **Script order:** `yt-script` (or `ig-reel`) -> `curiosity-loop` -> `code-video-director` -> render
  -> `yt-package` / `yt-seo` / `ig-caption` / `fb-reels` -> `youtube-publisher` upload (private while
  `ENABLE_PUBLIC_UPLOAD` is unset).
- **Never commit secrets:** OAuth tokens and client secrets live in GitHub Secrets only.
