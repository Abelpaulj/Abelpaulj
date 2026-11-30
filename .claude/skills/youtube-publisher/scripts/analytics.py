#!/usr/bin/env python3
"""Per-video retention and views from the YouTube Analytics API v2 (reports.query).

Usage: analytics.py --start 2026-11-01 --end 2026-11-29 [--video ID ...]
Prints JSON rows: video, views, averageViewPercentage, averageViewDuration,
estimatedMinutesWatched, likes, subscribersGained.

Impressions and impressions CTR are NOT available here; the Analytics API does not
expose them. Use reach.py (YouTube Reporting API) for those.
Needs scope https://www.googleapis.com/auth/yt-analytics.readonly on the refresh token.
"""
import argparse
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _yt  # noqa: E402

METRICS = "views,averageViewPercentage,averageViewDuration,estimatedMinutesWatched,likes,subscribersGained"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--start", required=True)
    p.add_argument("--end", required=True)
    p.add_argument("--video", nargs="*", default=[])
    p.add_argument("--max", type=int, default=200)
    a = p.parse_args()
    q = {"ids": "channel==MINE", "startDate": a.start, "endDate": a.end,
         "metrics": METRICS, "dimensions": "video", "sort": "-views", "maxResults": a.max}
    if a.video:
        q["filters"] = "video==" + ",".join(a.video)
    token = _yt.access_token()
    res = _yt.request("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(q), token)
    cols = [h["name"] for h in res.get("columnHeaders", [])]
    print(json.dumps([dict(zip(cols, r)) for r in res.get("rows", [])], indent=2))


if __name__ == "__main__":
    main()
