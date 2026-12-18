#!/usr/bin/env python3
"""Fetch the private voice reference from Google Drive and upload results back. Stdlib only.

Env (GitHub Secrets): DRIVE_CLIENT_ID, DRIVE_CLIENT_SECRET, DRIVE_REFRESH_TOKEN
(falls back to YOUTUBE_CLIENT_ID / YOUTUBE_CLIENT_SECRET / YOUTUBE_REFRESH_TOKEN if the
same token also carries a Drive scope). Scope needed: drive.readonly to fetch,
drive.file to upload.

  drive_io.py fetch FILE_ID OUT_PATH
  drive_io.py upload FOLDER_ID FILE [FILE ...]
"""
import json, mimetypes, os, sys, urllib.parse, urllib.request, uuid

def env(name):
    v = os.environ.get("DRIVE_" + name) or os.environ.get("YOUTUBE_" + name)
    if not v: sys.exit(f"missing secret DRIVE_{name}")
    return v

def token():
    data = urllib.parse.urlencode({"client_id": env("CLIENT_ID"), "client_secret": env("CLIENT_SECRET"),
                                   "refresh_token": env("REFRESH_TOKEN"), "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", data, timeout=30) as r:
        return json.load(r)["access_token"]

def fetch(file_id, out):
    req = urllib.request.Request(f"https://www.googleapis.com/drive/v3/files/{file_id}?alt=media",
                                 headers={"Authorization": "Bearer " + token()})
    with urllib.request.urlopen(req, timeout=120) as r, open(out, "wb") as f:
        f.write(r.read())
    print(f"fetched reference clip ({os.path.getsize(out)} bytes)")

def upload(folder, paths):
    tok = token()
    for p in paths:
        b = uuid.uuid4().hex
        meta = json.dumps({"name": os.path.basename(p), "parents": [folder]})
        mime = mimetypes.guess_type(p)[0] or "application/octet-stream"
        body = (f"--{b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}\r\n"
                f"--{b}\r\nContent-Type: {mime}\r\n\r\n").encode() + open(p, "rb").read() + f"\r\n--{b}--".encode()
        req = urllib.request.Request("https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id",
                                     data=body, method="POST", headers={"Authorization": "Bearer " + tok,
                                     "Content-Type": f"multipart/related; boundary={b}"})
        with urllib.request.urlopen(req, timeout=600) as r:
            print("uploaded", os.path.basename(p), json.load(r)["id"])

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "fetch" and len(sys.argv) == 4: fetch(sys.argv[2], sys.argv[3])
    elif cmd == "upload" and len(sys.argv) >= 4: upload(sys.argv[2], sys.argv[3:])
    else: sys.exit(__doc__)
