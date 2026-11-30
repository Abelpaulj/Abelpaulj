---
name: fb-reels
description: Adapt a clean master MP4 and caption for Facebook Page Reels (monetisation track, 1,000+ followers). Use when a Reel or vertical cut is being published to the Facebook Page, or for "post this to Facebook", "FB caption".
---

# Facebook Page Reels

Input: the clean master render (never a file downloaded back from Instagram or TikTok).

## Video checks (all must pass)

- 1080x1920, 9:16, H.264 + AAC. No watermark, no other platform's logo or end card.
- Loudness -14 LUFS integrated (true peak at or below -1 dBTP).
- Text and faces inside the vertical safe zone used by `code-video-director`:
  x 90..950, y 240..1470.

```sh
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,codec_name -of csv=p=0 master.mp4
ffmpeg -hide_banner -i master.mp4 -af loudnorm=I=-14:TP=-1:LRA=11:print_format=summary -f null - 2>&1 | grep -E "Input Integrated|Input True Peak"
# normalise if off target (two-pass is better; one-pass is acceptable for speech):
ffmpeg -i master.mp4 -c:v copy -af loudnorm=I=-14:TP=-1:LRA=11 -c:a aac -b:a 192k fb_reel.mp4
```

## Post text rules

1. **No URLs in the post body.** Put any link in the first comment only.
2. **First 2 lines under 110 characters combined.** They are what shows before "See more",
   so the hook goes there.
3. **One friend-share CTA**, e.g. "Send this to the friend who still thinks chargers are just wires."
   Not "like and follow".
4. **Max 3 hashtags**, specific to the topic (#powerelectronics, not #viral or #fyp).
5. **Humanised:** zero em dashes, no AI-slop phrasing. Run the `ig-human` skill
   (`detect.py` then `humanize.py`) on the final text and fix whatever it flags.

## Output

```
POST:
<line 1>
<line 2>
<body, optional, short>
<friend-share CTA>
#tag1 #tag2 #tag3

FIRST COMMENT:
<link, if any>

CHECKS: resolution ok | LUFS -14.x | 2-line length NN chars | hashtags N | em dashes 0 | URLs in body 0
```

Monetisation note: Facebook's eligibility rules (follower count, originality, the program
name) change often. Check the Page's Professional Dashboard rather than trusting the
1,000-follower figure. Reposting unedited content that is also on other platforms can count
as "unoriginal", so each FB cut should have its own caption and hook line.
