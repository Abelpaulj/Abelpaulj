#!/usr/bin/env python3
"""Upload an MP4 with videos.insert (resumable), then optionally set its thumbnail.

Usage: upload.py VIDEO.mp4 META.json [--thumbnail THUMB.png|jpg] [--dry-run]

META.json:
  {"title": "...", "description": "...", "tags": ["..."], "categoryId": "28",
   "privacyStatus": "private|unlisted|public", "publishAt": "2026-12-02T11:00:00Z"}

Privacy guard: anything other than "private" (and any publishAt) is ignored unless the
env var ENABLE_PUBLIC_UPLOAD=true. Note: Google force-locks uploads from an UNAUDITED
API project to private no matter what you send, until the project passes the YouTube
API compliance audit.
"""
import argparse
import json
import mimetypes
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _yt  # noqa: E402

CHUNK = 8 * 1024 * 1024  # 8 MiB, multiple of 256 KiB as the API requires


def build_body(meta):
    want = meta.get("privacyStatus", "private")
    status = {
        "privacyStatus": "private",
        "selfDeclaredMadeForKids": False,
        "containsSyntheticMedia": True,  # AI voice/visuals disclosure
    }
    if _yt.public_upload_enabled():
        if want in ("private", "unlisted", "public"):
            status["privacyStatus"] = want
        if meta.get("publishAt"):  # scheduled publish requires private + publishAt
            status["privacyStatus"] = "private"
            status["publishAt"] = meta["publishAt"]
    return {
        "snippet": {
            "title": meta["title"][:100],
            "description": meta.get("description", "")[:5000],
            "tags": meta.get("tags", []),
            "categoryId": str(meta.get("categoryId", "28")),  # Science & Technology
            "defaultLanguage": meta.get("defaultLanguage", "en"),
            "defaultAudioLanguage": meta.get("defaultAudioLanguage", "en"),
        },
        "status": status,
    }


def upload(video, body, token):
    size = os.path.getsize(video)
    headers, _ = _yt.request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        token, method="POST", body=body, raw=True,
        headers={"X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    url = headers["Location"]
    with open(video, "rb") as f:
        start = 0
        while start < size:
            chunk = f.read(CHUNK)
            end = start + len(chunk) - 1
            import urllib.error
            import urllib.request
            _yt._check_host(url)
            req = urllib.request.Request(url, data=chunk, method="PUT", headers={
                "Authorization": f"Bearer {token}",
                "Content-Length": str(len(chunk)),
                "Content-Range": f"bytes {start}-{end}/{size}"})
            try:
                with urllib.request.urlopen(req, timeout=600) as r:
                    return json.load(r)  # 200/201 = finished
            except urllib.error.HTTPError as e:
                if e.code != 308:  # 308 Resume Incomplete = keep going
                    _yt.die(f"upload chunk failed: HTTP {e.code} {e.read().decode(errors='replace')[:500]}")
                rng = e.headers.get("Range")
                start = int(rng.split("-")[1]) + 1 if rng else 0
                f.seek(start)
    _yt.die("upload ended without a final response")


def set_thumbnail(video_id, path, token):
    if os.path.getsize(path) > 2 * 1024 * 1024:
        _yt.die("thumbnail must be under 2 MB")
    ctype = mimetypes.guess_type(path)[0] or "image/png"
    with open(path, "rb") as f:
        return _yt.request(
            f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={video_id}&uploadType=media",
            token, method="POST", body=f.read(), headers={"Content-Type": ctype})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("meta")
    p.add_argument("--thumbnail")
    p.add_argument("--dry-run", action="store_true", help="print the request body, upload nothing")
    a = p.parse_args()
    body = build_body(json.load(open(a.meta)))
    if a.dry_run:
        print(json.dumps({"dry_run": True, "public_upload_enabled": _yt.public_upload_enabled(),
                          "body": body}, indent=2))
        return
    token = _yt.access_token()
    res = upload(a.video, body, token)
    out = {"id": res["id"], "privacy": res["status"]["privacyStatus"],
           "studio_url": f"https://studio.youtube.com/video/{res['id']}/edit"}
    if res["status"].get("uploadStatus") == "rejected":
        out["warning"] = res["status"].get("rejectionReason")
    if a.thumbnail:
        set_thumbnail(res["id"], a.thumbnail, token)
        out["thumbnail"] = "set"
    print(json.dumps(out))


if __name__ == "__main__":
    main()
