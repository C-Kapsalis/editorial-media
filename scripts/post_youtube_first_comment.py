#!/usr/bin/env python3
"""Post Grok-written first comments on recently published channel Shorts.

Flow:
  1. Read queue/*.json for title + pinComment
  2. List recent uploads on the channel (YouTube Data API)
  3. Match by exact title
  4. If no channel-owned top comment yet matching pinComment prefix, insert
  5. Record success in comments/posted.json so we never double-post

Auth (repo secrets):
  YOUTUBE_CLIENT_ID
  YOUTUBE_CLIENT_SECRET
  YOUTUBE_REFRESH_TOKEN

Optional:
  YOUTUBE_CHANNEL_ID  (if unset, uses mine=True)
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

QUEUE_DIR = Path("queue")
STATE_PATH = Path("comments/posted.json")
API = "https://www.googleapis.com/youtube/v3"
TOKEN_URL = "https://oauth2.googleapis.com/token"


def http_json(method: str, url: str, data: dict | None = None, headers: dict | None = None) -> dict:
    body = None
    hdrs = dict(headers or {})
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        hdrs.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=body, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} {url}: {err}") from e


def refresh_access_token() -> str:
    client_id = os.environ["YOUTUBE_CLIENT_ID"]
    client_secret = os.environ["YOUTUBE_CLIENT_SECRET"]
    refresh = os.environ["YOUTUBE_REFRESH_TOKEN"]
    form = urllib.parse.urlencode(
        {
            "client_id": client_id,
            "client_secret": client_secret,
            "refresh_token": refresh,
            "grant_type": "refresh_token",
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        TOKEN_URL,
        data=form,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    token = payload.get("access_token")
    if not token:
        raise RuntimeError(f"No access_token in refresh response: {payload}")
    return token


def load_queue() -> list[dict]:
    items = []
    for p in sorted(QUEUE_DIR.glob("*.json")):
        if p.name.startswith("."):
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        title = str(data.get("title") or "").strip()
        pin = str(data.get("pinComment") or "").strip()
        if title and pin:
            items.append({"id": data.get("id"), "title": title, "pinComment": pin})
    return items


def load_state() -> dict:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {"by_video_id": {}, "by_title": {}}


def save_state(state: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def list_recent_uploads(token: str, max_results: int = 25) -> list[dict]:
    """Return [{videoId, title}] for recent channel uploads."""
    # channels.list mine=true -> uploads playlist
    ch = http_json(
        "GET",
        f"{API}/channels?part=contentDetails&mine=true",
        headers={"Authorization": f"Bearer {token}"},
    )
    items = ch.get("items") or []
    if not items:
        raise RuntimeError("channels.list mine=true returned no channel — check OAuth scopes/account")
    uploads = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    pl = http_json(
        "GET",
        f"{API}/playlistItems?part=snippet&playlistId={urllib.parse.quote(uploads)}"
        f"&maxResults={max_results}",
        headers={"Authorization": f"Bearer {token}"},
    )
    out = []
    for it in pl.get("items") or []:
        sn = it.get("snippet") or {}
        vid = (sn.get("resourceId") or {}).get("videoId")
        title = (sn.get("title") or "").strip()
        if vid and title:
            out.append({"videoId": vid, "title": title})
    return out


def already_commented_by_me(token: str, video_id: str, text_prefix: str) -> bool:
    """Cheap check: look at recent top comments for our text."""
    q = urllib.parse.urlencode(
        {
            "part": "snippet",
            "videoId": video_id,
            "maxResults": "20",
            "order": "time",
            "textFormat": "plainText",
        }
    )
    data = http_json(
        "GET",
        f"{API}/commentThreads?{q}",
        headers={"Authorization": f"Bearer {token}"},
    )
    needle = text_prefix[:80].lower()
    for it in data.get("items") or []:
        top = ((it.get("snippet") or {}).get("topLevelComment") or {}).get("snippet") or {}
        body = (top.get("textOriginal") or "").lower()
        if needle and needle in body:
            return True
    return False


def insert_comment(token: str, video_id: str, text: str) -> str:
    body = {
        "snippet": {
            "videoId": video_id,
            "topLevelComment": {"snippet": {"textOriginal": text}},
        }
    }
    data = http_json(
        "POST",
        f"{API}/commentThreads?part=snippet",
        data=body,
        headers={"Authorization": f"Bearer {token}"},
    )
    cid = data.get("id") or ""
    return cid


def main() -> int:
    for key in ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN"):
        if not os.environ.get(key):
            print(f"Missing secret {key} — skip (see comments/README.md)", file=sys.stderr)
            return 0

    queue = load_queue()
    if not queue:
        print("No queue items with pinComment")
        return 0

    by_title = {q["title"]: q for q in queue}
    state = load_state()
    token = refresh_access_token()
    uploads = list_recent_uploads(token)

    posted = 0
    for up in uploads:
        title = up["title"]
        vid = up["videoId"]
        if vid in state.get("by_video_id", {}):
            continue
        item = by_title.get(title)
        if not item:
            continue
        text = item["pinComment"]
        if already_commented_by_me(token, vid, text):
            state.setdefault("by_video_id", {})[vid] = {
                "title": title,
                "queueId": item.get("id"),
                "skipped": "already_present",
            }
            print(f"Skip (already present): {title} ({vid})")
            continue
        try:
            cid = insert_comment(token, vid, text)
        except Exception as e:
            print(f"FAIL {title} ({vid}): {e}", file=sys.stderr)
            continue
        state.setdefault("by_video_id", {})[vid] = {
            "title": title,
            "queueId": item.get("id"),
            "commentThreadId": cid,
        }
        state.setdefault("by_title", {})[title] = vid
        posted += 1
        print(f"Posted first comment on {title} ({vid}) thread={cid}")

    save_state(state)
    print(f"Done. newly_posted={posted}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
