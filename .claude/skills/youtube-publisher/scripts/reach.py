#!/usr/bin/env python3
"""Thumbnail impressions and impressions CTR per video, via the YouTube Reporting API.

The Analytics API cannot return impressions/CTR; the bulk "reach" report can.
Usage:
  reach.py setup                   # create the reporting job once (idempotent)
  reach.py fetch [--since 2026-11-01] [--video ID ...]
Reports are generated daily by YouTube, starting roughly 1-2 days after the job exists,
so run `setup` as early as possible. Needs scope yt-analytics.readonly.

Columns are detected by name; if Google renames them, the script stops with a clear
error listing the columns it did find rather than guessing.
"""
import argparse
import csv
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _yt  # noqa: E402

BASE = "https://youtubereporting.googleapis.com/v1"
REPORT_TYPE = os.environ.get("YT_REACH_REPORT_TYPE", "channel_reach_basic_a1")


def find_job(token):
    jobs = _yt.request(f"{BASE}/jobs", token).get("jobs", [])
    return next((j for j in jobs if j.get("reportTypeId") == REPORT_TYPE), None)


def setup(token):
    job = find_job(token)
    if not job:
        types = [t["id"] for t in _yt.request(f"{BASE}/reportTypes", token).get("reportTypes", [])]
        if REPORT_TYPE not in types:
            _yt.die(f"report type {REPORT_TYPE} not offered; available: {types}")
        job = _yt.request(f"{BASE}/jobs", token, method="POST",
                          body={"reportTypeId": REPORT_TYPE, "name": "pipeline-reach"})
    print(json.dumps({"job_id": job["id"], "reportTypeId": REPORT_TYPE}))


def pick(cols, *cands):
    for c in cands:
        if c in cols:
            return c
    return None


def fetch(token, since, videos):
    job = find_job(token) or _yt.die("no reach job yet; run `reach.py setup` first")
    url = f"{BASE}/jobs/{job['id']}/reports"
    if since:
        url += f"?startTimeAtOrAfter={since}T00:00:00Z"
    reports = _yt.request(url, token).get("reports", [])
    if not reports:
        print(json.dumps({"rows": [], "note": "no reports generated yet (wait 1-2 days after setup)"}))
        return
    agg = {}
    max_ctr = 0.0
    for rep in reports:
        _, data = _yt.request(rep["downloadUrl"], token, raw=True)
        rows = list(csv.DictReader(io.StringIO(data.decode("utf-8"))))
        if not rows:
            continue
        cols = rows[0].keys()
        vid = pick(cols, "video_id")
        imp = pick(cols, "video_thumbnail_impressions")
        ctr = pick(cols, "video_thumbnail_impressions_ctr")
        if not (vid and imp and ctr):
            _yt.die(f"unexpected columns in {REPORT_TYPE}: {sorted(cols)}")
        for r in rows:
            v = r[vid]
            if videos and v not in videos:
                continue
            n = float(r[imp] or 0)
            a = agg.setdefault(v, {"impressions": 0.0, "clicks": 0.0})
            a["impressions"] += n
            c = float(r[ctr] or 0)
            max_ctr = max(max_ctr, c)
            a["clicks"] += n * c
    # CTR column may be a ratio (0.05) or already a percent (5.0); detect from the data.
    scale = 1 if max_ctr > 1 else 100
    out = [{"video": v, "impressions": int(a["impressions"]),
            "impressionsCtrPct": round(scale * a["clicks"] / a["impressions"], 2) if a["impressions"] else None}
           for v, a in sorted(agg.items(), key=lambda kv: -kv[1]["impressions"])]
    print(json.dumps(out, indent=2))


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("setup")
    f = sub.add_parser("fetch")
    f.add_argument("--since")
    f.add_argument("--video", nargs="*", default=[])
    a = p.parse_args()
    token = _yt.access_token()
    if a.cmd == "setup":
        setup(token)
    else:
        fetch(token, a.since, set(a.video))


if __name__ == "__main__":
    main()
