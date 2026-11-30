"""Shared helpers: OAuth access token from env vars, JSON/HTTP calls. Stdlib only.

Credentials come ONLY from environment variables (GitHub Secrets in CI):
  YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN
Nothing is ever written to disk, and tokens are never printed.
Only Google hosts are contacted: oauth2.googleapis.com, www.googleapis.com,
youtubeanalytics.googleapis.com, youtubereporting.googleapis.com.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

ALLOWED_HOSTS = {
    "oauth2.googleapis.com",
    "www.googleapis.com",
    "youtubeanalytics.googleapis.com",
    "youtubereporting.googleapis.com",
}


def die(msg, code=1):
    print(json.dumps({"error": msg}), file=sys.stderr)
    sys.exit(code)


def _check_host(url):
    host = urllib.parse.urlparse(url).hostname
    if host not in ALLOWED_HOSTS:
        die(f"refusing to contact non-Google host: {host}")


def access_token():
    missing = [k for k in ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN")
               if not os.environ.get(k)]
    if missing:
        die(f"missing env vars: {', '.join(missing)} (set them as GitHub Secrets)")
    data = urllib.parse.urlencode({
        "client_id": os.environ["YOUTUBE_CLIENT_ID"],
        "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
        "refresh_token": os.environ["YOUTUBE_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    try:
        with urllib.request.urlopen("https://oauth2.googleapis.com/token", data, timeout=30) as r:
            return json.load(r)["access_token"]
    except urllib.error.HTTPError as e:
        # Do not echo the request; the body only says invalid_grant etc.
        die(f"token refresh failed: HTTP {e.code} {e.read().decode(errors='replace')[:300]}")


def request(url, token, method="GET", body=None, headers=None, raw=False, timeout=120):
    _check_host(url)
    h = {"Authorization": f"Bearer {token}"}
    data = None
    if body is not None:
        if isinstance(body, (bytes, bytearray)):
            data = bytes(body)
        else:
            data = json.dumps(body).encode()
            h["Content-Type"] = "application/json; charset=UTF-8"
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            payload = r.read()
            if raw:
                return r.headers, payload
            return json.loads(payload) if payload else {}
    except urllib.error.HTTPError as e:
        die(f"{method} {urllib.parse.urlparse(url).path} -> HTTP {e.code}: "
            f"{e.read().decode(errors='replace')[:800]}")


def public_upload_enabled():
    return os.environ.get("ENABLE_PUBLIC_UPLOAD", "false").strip().lower() in ("1", "true", "yes")
